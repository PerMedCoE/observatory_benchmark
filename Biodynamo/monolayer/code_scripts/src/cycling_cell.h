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

#ifndef CYCLING_CELL_H_
#define CYCLING_CELL_H_

#include "biodynamo.h"
#include "core/agent/cell.h"

namespace bdm {

// In this example our cell have 4 total states which they can exist in.
enum CellState { kG1, kS, kG2, kM };

class CyclingCell : public Cell {  // our object extends the Cell object
                                   // create the header with our new data member
  BDM_AGENT_HEADER(CyclingCell, Cell, 1);

 public:
  CyclingCell() {}
  explicit CyclingCell(const Real3& position) : Base(position) {}
  virtual ~CyclingCell() {}

  /// If CyclingCell divides, the daughter has to initialize its attributes
  void Initialize(const NewAgentEvent& event) override {
    Base::Initialize(event);

    if (auto* mother = dynamic_cast<CyclingCell*>(event.existing_agent)) {
      vmax_ = mother->vmax_;
      vinit_ = mother->vinit_;
      if (event.GetUid() == CellDivisionEvent::kUid) {
        cycle_ = CellState::kG1;
        cycle_time_ = 0;
      } else {
        cycle_ = mother->cycle_;
        cycle_time_ = mother->cycle_time_;
      }
    }
  }

  // getter and setter for cells current phase of cell cycle
  // keeps track of cells current state
  void SetCycle(CellState c) { cycle_ = c; }
  CellState GetCycle() const { return cycle_; }

  // getter and setter for cells maximum volume
  // in this case cells have a maximum volume they can reach before having to
  // divide thus we set it here.
  void SetVmax(real_t vm) { vmax_ = vm; }
  real_t GetVmax() const { return vmax_; }

  // getter and setter for cells initial volume
  // cells initial volume needs to be handle during simulation so is simply
  // stored here and kept within the agents themselves. Especially important if
  // one wishes to have multiple agents which divide differently/ different
  // initial conditions.
  void SetVinit(real_t vi) { vinit_ = vi; }
  real_t GetVinit() const { return vinit_; }

  // getter and setter for cells current cycle time
  void SetCycleTime(real_t time) { cycle_time_ = time; }
  real_t GetCycleTime() const { return cycle_time_; }

 private:
  CellState cycle_ = CellState::kG1;  // what state is the cell in?
  real_t vmax_ = 0;     // maximum volume the cell can reach before dividing
  real_t vinit_ = 0;    // initial volume of the cell
  real_t cycle_time_ = 0;
};

}  // namespace bdm

#endif  // CYCLING_CELL_H_
