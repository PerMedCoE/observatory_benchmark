// -----------------------------------------------------------------------------
//
// Copyright (C) 2021 CERN & University of Surrey for the benefit of the
// BioDynaMo collaboration. All Rights Reserved.
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
//
// See the LICENSE file distributed with this work for details.
// See the NOTICE file distributed with this work for additional information
// regarding copyright ownership.
//
// -----------------------------------------------------------------------------

#ifndef EVALUATE_H_
#define EVALUATE_H_

#include <TAxis.h>
#include <TLegend.h>
#include <TMultiGraph.h>
#include <cmath>
#include <vector>
#include "biodynamo.h"
#include "sim_param.h"

using namespace bdm::experimental;

namespace bdm {

inline real_t GetTumorDiameter(Simulation* sim) {
  auto* rm = sim->GetResourceManager();
  std::vector<const Agent*> cells;
  rm->ForEachAgent([&](Agent* agent) { cells.push_back(agent); });

  real_t diameter = 0;
  for (size_t i = 0; i < cells.size(); ++i) {
    const Agent* lhs = cells[i];
    diameter = std::max(diameter, lhs->GetDiameter());
    for (size_t j = i + 1; j < cells.size(); ++j) {
      const Agent* rhs = cells[j];
      const auto& lhs_pos = lhs->GetPosition();
      const auto& rhs_pos = rhs->GetPosition();
      const real_t dx = lhs_pos[0] - rhs_pos[0];
      const real_t dy = lhs_pos[1] - rhs_pos[1];
      const real_t center_distance = std::hypot(dx, dy);
      const real_t radii = 0.5 * (lhs->GetDiameter() + rhs->GetDiameter());
      diameter = std::max(diameter, center_distance + radii);
    }
  }
  return diameter;
}

inline real_t GetCellDensityMm2(Simulation* sim) {
  auto* rm = sim->GetResourceManager();
  const real_t num_cells = static_cast<real_t>(rm->GetNumAgents());
  if (num_cells == 0) {
    return 0;
  }

  const auto* sparam = sim->GetParam()->Get<SimParam>();
  const real_t diameter_um =
      std::max(GetTumorDiameter(sim), sparam->cell_diam);
  const real_t radius_mm = diameter_um / 2000.0;
  const real_t area_mm2 = Math::kPi * radius_mm * radius_mm;
  return num_cells / area_mm2;
}

inline void SetupResultCollection(Simulation* sim) {
  auto* ts = sim->GetTimeSeries();

  // Monolayer size
  auto get_env_dims = [](Simulation* sim) {
    auto* env = dynamic_cast<UniformGridEnvironment*>(sim->GetEnvironment());
    real_t env_dim_x, env_dim_y;
    env_dim_x = env->GetDimensions()[1] - env->GetDimensions()[0];
    env_dim_y = env->GetDimensions()[3] - env->GetDimensions()[2];
    return std::max(env_dim_x, env_dim_y);
  };

  // Number of cells
  auto get_num_cells = [](Simulation* sim) {
    auto* rm = sim->GetResourceManager();
    return static_cast<real_t>(rm->GetNumAgents());
  };

  // Time in days
  auto get_time = [](Simulation* sim) {
    auto* scheduler = sim->GetScheduler();
    const auto* param = sim->GetParam();
    const auto* sparam = param->Get<SimParam>();
    return (real_t)(sparam->t0 + scheduler->GetSimulatedTime() / 24.);
  };

  // Add collectors
  ts->AddCollector("total_cells", get_num_cells, get_time);
  ts->AddCollector("env_dims", get_env_dims, get_time);
  ts->AddCollector("tumor_diameter", GetTumorDiameter, get_time);
  ts->AddCollector("cell_density_mm2", GetCellDensityMm2, get_time);
}

inline void ExportResults(const bool plot_legend = true,
                          const std::string& filename = "result") {
  constexpr real_t kPlotStartDay = 0;
  constexpr real_t kPlotEndDay = 27;

  // Prerequisites
  const std::string folder = Simulation::GetActive()->GetOutputDir();
  auto* ts = Simulation::GetActive()->GetTimeSeries();
  TimeSeries allts;

  // Add simulated data
  allts.Add(*ts, Concat("i", 0));

  // Add experimental data from Figure 1 from Drasdo and Hoehme (2005)
  allts.Add("experimental_data",
            {336 / 24., 386 / 24., 408 / 24., 481 / 24., 506 / 24., 646 / 24.},
            {1140, 1400, 1590, 2040, 2250, 3040});

  // Initialize line graph
  LineGraph lg(&allts, "", "Time [days]", "2D Monolayer size (um)", plot_legend,
               nullptr, 350, 250);

  // Add simulated data
  lg.Add(Concat("env_dims-i", 0), "Sim data env size", "LP", kBlue, 0.2, kSolid, 2,
         kBlue, 0.7, kFullCircle, 0.5);

  // Add simulated data
  lg.Add(Concat("tumor_diameter-i", 0), "Sim data tumor diameter", "LP", kGreen, 0.2, kSolid, 2,
         kGreen, 0.7, kFullCircle, 0.5);

  // Add style for exp data
  lg.Add("experimental_data", "Exp data ", "LP", kBlack, 0.2, kSolid, 2, kBlack,
         0.7, kFullCircle, 0.5);

  // Add legend
  if (plot_legend) {
    lg.SetLegendPosNDC(0.1, 0.7, 0.3, 0.9);
  }

  // Save plot
  lg.Draw();
  lg.GetTMultiGraph()->GetXaxis()->SetLimits(kPlotStartDay, kPlotEndDay);
  lg.SaveAs(Concat(folder, "/", filename), {".pdf", ".png"});

  // Plot cell density separately because it has different units and scale.
  LineGraph density_lg(&allts, "", "Time [days]",
                       "Cell density [cells/mm^2]", plot_legend, nullptr, 350,
                       250);
  density_lg.Add(Concat("cell_density_mm2-i", 0), "Cell density", "LP", kRed,
                 0.2, kSolid, 2, kRed, 0.7, kFullCircle, 0.5);
  if (plot_legend) {
    density_lg.SetLegendPosNDC(0.1, 0.7, 0.3, 0.9);
  }
  density_lg.Draw();
  density_lg.GetTMultiGraph()->GetXaxis()->SetLimits(kPlotStartDay,
                                                     kPlotEndDay);
  density_lg.SaveAs(Concat(folder, "/", filename, "-cell-density"),
                    {".pdf", ".png"});

  // Save data
  ts->SaveJson(Concat(folder, "/monolayer_growth.json"));
}

}  // namespace bdm

#endif  // EVALUATE_H_
