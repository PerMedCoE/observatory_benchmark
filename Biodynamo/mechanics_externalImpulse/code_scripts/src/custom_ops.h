#ifndef CUSTOM_OPS_H_
#define CUSTOM_OPS_H_

#include "biodynamo.h"
#include "moving_cell.h"

namespace bdm {

struct TrackPosition : public StandaloneOperationImpl { // Make standalone instead of per agent so we can schedule it before each simulation step
  BDM_OP_HEADER(TrackPosition);

  void operator()() override {
    auto* rm = Simulation::GetActive()->GetResourceManager();

    rm->ForEachAgent([&](Agent* agent) {
      if (auto* cell = bdm_static_cast<Moving_cell*>(agent)) {
        (*positions_)[cell->GetId()].push_back(cell->GetPosition());
      }
    });
  }

  std::vector<std::vector<Double3>>* positions_ = nullptr;
};

struct TrackSpeed : public StandaloneOperationImpl {
  BDM_OP_HEADER(TrackSpeed);

  void operator()() override {
    auto* rm = Simulation::GetActive()->GetResourceManager();

    rm->ForEachAgent([&](Agent* agent) {
      if (auto* cell = bdm_static_cast<Moving_cell*>(agent)) {
        (*speeds_)[cell->GetId()].push_back(cell->GetSpeed());
      }
    });
  }

  std::vector<std::vector<Double3>>* speeds_ = nullptr;
};

}  // namespace bdm

#endif
