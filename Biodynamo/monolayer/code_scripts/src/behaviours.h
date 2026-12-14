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

#ifndef BEHAVIOURS_H_
#define BEHAVIOURS_H_

#include "biodynamo.h"
#include "core/behavior/behavior.h"
#include "cycling_cell.h"
#include "sim_param.h"

namespace bdm {

// Define growth behaviour
struct GrowthAndCellCycle : public Behavior {
  BDM_BEHAVIOR_HEADER(GrowthAndCellCycle, Behavior, 1);

  GrowthAndCellCycle() { AlwaysCopyToNew(); }
  virtual ~GrowthAndCellCycle() {}

  void Run(Agent* agent) override {
    if (auto* cell = dynamic_cast<CyclingCell*>(agent)) {
      const auto* param = Simulation::GetActive()->GetParam();
      const auto* sparam = param->Get<SimParam>();
      const real_t time_step = param->simulation_time_step;
      const real_t cycle_time = cell->GetCycleTime() + time_step;
      cell->SetCycleTime(cycle_time);

      if (cycle_time <= 7.0) {
        cell->SetCycle(CellState::kG1);
      } else if (cycle_time <= 13.0) {
        cell->SetCycle(CellState::kS);
      } else if (cycle_time <= 18.0) {
        cell->SetCycle(CellState::kG2);
      } else {
        cell->SetCycle(CellState::kM);
        int neighbours_counter = 0;
        auto* ctxt = Simulation::GetActive()->GetExecutionContext();
        auto check_surrounding_cells =
            L2F([&](Agent* neighbor, real_t squared_distance) {
              neighbours_counter++;
            });
        ctxt->ForEachNeighbor(check_surrounding_cells, *cell,
          (pow(cell->GetDiameter(), 2)));
        // Divide only if the number  of neighbours doesn't exceed a
        // predefined threshold (might represent direct contact signal,
        // pressure, etc)
        if (neighbours_counter <= sparam->neighbours_threshold) {
          cell->SetCycle(CellState::kG1);
          cell->SetCycleTime(0);
          auto* random = Simulation::GetActive()->GetRandom();
          const real_t theta = 2.0 * Math::kPi * random->Uniform(0, 1);
          // phi = pi/2 constrains the division axis to the xy plane.
          cell->Divide(1.0, Math::kPi / 2.0, theta);
        }
      }

      // This comes from the growth model based on the cell cycle time
      if (cell->GetCycle() == CellState::kS ||
          cell->GetCycle() == CellState::kG2) {
        const real_t volume_factor =
            -0.00908 * pow(cycle_time, 2.0) + 0.316 * cycle_time - 0.752;
        const real_t volume = cell->GetVinit() * volume_factor;
        cell->SetVolume(volume > cell->GetVmax() ? cell->GetVmax() : volume);
      }
    }
  }
};

}  // namespace bdm

#endif  // BEHAVIOURS_H_
