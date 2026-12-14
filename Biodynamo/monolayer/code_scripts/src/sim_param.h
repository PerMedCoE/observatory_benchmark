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

#ifndef SIM_PARAM_H_
#define SIM_PARAM_H_

#include "biodynamo.h"

namespace bdm {

// Parameters specific for this simulation
struct SimParam : public ParamGroup {
  BDM_PARAM_GROUP_HEADER(SimParam, 1);
  // Cell diameter
  real_t cell_diam = 20.; // µm

  // Frequency of time series information extraction
  size_t ts_freq = 200; // Every 20 hours if the time step is 0.1 hours

  // Total simulation time in hours (27 days)
  size_t total_time = 27 * 24;

  // Initial time in days (for plotting purposes)
  real_t t0 = 0.;

  // Forces: attraction coeff default 1
  real_t attraction_coeff = 1.0;

  // Forces: repulsion coeff default 2
  real_t repulsion_coeff = 2.0;

  // Threshold for cell division depending on how "filled" the surrounding is
  int neighbours_threshold = 4;
};

}  // namespace bdm

#endif  // SIM_PARAM_H_
