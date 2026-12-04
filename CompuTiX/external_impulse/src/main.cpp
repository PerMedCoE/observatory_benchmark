// CompuTiX - computational library for tissue simulations.
// Source: https://gitlab.inria.fr/computix/computix
// Copyright (C) 2025 INRIA
//
// This file is part of CompuTiX.
//
// CompuTiX is free software: you can redistribute it and/or modify
// it under the terms of the GNU Affero General Public License as published
// by the Free Software Foundation, version 3 of the License.
//
// CompuTiX is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU Affero General Public License for more details.
//
// You should have received a copy of the GNU Affero General Public License
// along with this program. If not, see <https://www.gnu.org/licenses/>.

//! \example CBM/Impulse/src/main.cpp
//! \section impulse Movement of a cell considering an initial external force and a friction force
//!
//! \subsection impulse_problem_statement Problem statement
//!
//! This simulation illustrates the movement of a cell given a homogeneous isotropic friction coefficient,
//! that mimics friction of a cell with the extracellular matrix in an idealised way,
//! after the instantaneous application of a fixed and constant force.
//!
//! \subsubsection impulse_problem_statement_equation_motion Equation of motion
//! The system to solve is then composed of the two equation of motion for velocity and position:
//! \f{align*}
//! \gamma \vec{v}(t) &= \vec{F}_\text{loc}(t)
//! \\ \frac{\mathrm{d}\vec{x}}{\mathrm{d}t}(t) &= \vec{v}(t)
//! \f}
//! with \f$\vec{ x }\f$ the position, \f$\vec{ v }\f$ the velocity, \f$\vec{F}_\text{loc}\f$ the external force and
//! \f$\gamma\f$ the friction coefficient with the external medium.
//!
//! \subsubsection impulse_problem_statement_force External force
//! The initial constant force is applied to an initially motionless sphere at time instant \f$t_0\f$, and then kept active for a time interval \f$\Delta t\f$:
//! \f[
//! F_{\text{loc}}(t) = F_0 \Theta(t-t_0) \Theta(\Delta t + t_0 - t)
//! \f]
//! with \f$\Theta(t)\f$ is Heaviside function.
//!
//! \subsubsection impulse_theoretical_prediction Theoretical predictions
//! Given the system follows overdamped dynamics, the sphere moves at the terminal velocity \f$v_\infty = F_\text{loc} / \gamma\f$ while the impulse is active and stops as soon as it is switched off:
//! \f{align*}
//!   \vec{v}(t) &= \frac{\vec{F}_\text{loc}}{\gamma} = \begin{pmatrix} 1.67 \cdot 10^{-4} & 0 & 0 \end{pmatrix} \, \unit{\micro\meter\per\second} \quad \text{for } t_0 < t < t_0 + \Delta T
//!   \\ \vec{x}(t \geq t_0 + \Delta T) &= \frac{\vec{F}_\text{loc}}{\gamma} \Delta T = \begin{pmatrix} 0.5 & 0 & 0 \end{pmatrix} \, \unit{\nano\meter}
//! \f}
//!
//! \subsubsection impulse_integration_scheme Explicit overdamped scheme
//! In the overdamped limit \f$m \to 0\f$ (i.e. \f$\tau = m / \gamma \ll \Delta t\f$), inertia is neglected and the external force is instantaneously balanced by the Stokes drag,
//! \f{align*}
//!    \vec{0} &= \vec{F}_\text{loc}(t) - \gamma \vec{v},
//! \\ \frac{\mathrm{d}\vec{x}}{\mathrm{d}t} &= \vec{v},
//! \f}
//! i.e. the velocity is an algebraic function of the external forces and only the position follows an ordinary differential equation.
//! The velocity is computed from the force balance at the beginning of the time-step and the position is then updated by the forward (explicit) Euler scheme,
//! \f{align*}
//!    \vec{v}_t &= \frac{\vec{F}_t}{\gamma}, \qquad \vec{F}_t = \vec{F}_\text{loc}(t),
//! \\ \vec{x}_{t+\Delta t} &= \vec{x}_t + \Delta t \; \vec{v}_t.
//! \f}
//! Note that the total force \f$\vec{F}_t\f$ does **not** include the Stokes drag, since the drag is the force that balances it.
//! The velocity is provided by \link CompuTiX::Actions::Elementary::Algebraic::Divide Divide\endlink and the position update by
//! \link CompuTiX::Actions::Integration::ForwardEuler ForwardEuler\endlink.
//!
//! \subsubsection impulse_switching Switching the impulse on and off
//! The simulation time \f$t\f$ is accumulated by repeated additions of \f$\Delta t\f$ and therefore carries round-off errors.
//! Comparing it directly with \f$t_0\f$ and \f$t_0 + \Delta T\f$ can apply the impulse one time-step too many or too few.
//! The switching times are therefore shifted by half a time-step, \f$t_0 - \Delta t / 2\f$ and \f$t_0 + \Delta T - \Delta t / 2\f$,
//! so that the impulse is applied during exactly \f$\Delta T / \Delta t\f$ time-steps.
//!
//! \subsection impulse_simulation_pipeline Simulation pipeline
//! The simulation consists of the following steps executed in a \link CompuTiX::Actions::OnActions::Loop Loop\endlink:
//! * Condition for termination (`OnActions::Triggers::ExecuteWhileLess`).
//! * Forces pipeline (`OnActions::And`):
//!      * Reset total force (`Elementary::Reset`).
//!      * Heaviside impulse (`OnActions::Queue`):
//!          * Check impulse has started (`OnActions::Triggers::ExecuteWhileLess`).
//!          * Check impulse has not ended (`OnActions::Triggers::ExecuteWhileLess`).
//!          * Apply external force \f$\vec{F}_\text{loc}\f$ (`Elementary::Algebraic::Add`).
//! * Write out data (`OnActions::Queue`):
//!      * Check output time (`OnActions::Triggers::ExecuteUntilLess`).
//!      * Write out spheres' DoFs (`IO::SimpleVTKWriter`).
//!      * Write out whole data to XML (`IO::Save`).
//!      * Increment frame counter (`Elementary::Algebraic::Increment`).
//!      * Advance output time (`Elementary::Algebraic::Add`).
//! * Integration pipeline (`OnActions::And`):
//!      * Compute velocity from force balance (`Elementary::Algebraic::Divide`).
//!      * Integrate position (`Integration::ForwardEuler`).
//! * Update time \f$t += dt\f$ (`Elementary::Algebraic::Add`).
//! * Store elapsed time (`OnActions::StoreElapsedTime`).
//!
//! \subsection impulse_flowchart Flowchart diagram
//! Flowchart diagram with all the states of the simulation pipeline.
//!
//! \startuml "Simulation flowchart"
//! !pragma useVerticalIf on
//! skinparam DefaultTextAlignment center
//! skinparam ConditionEndStyle hline
//! start
//! partition "Simulation\nOnActions::And" {
//!     partition "Loop\nOnActions::Loop" {
//!         while( true )
//!             if( Check simulation time\nOnActions::Triggers::ExecuteWhileLess ) then( false )
//!                 break
//!             else( true )
//!                 partition "Forces pipeline\nOnActions::And" {
//!                     :Reset total force\nElementary::Reset;
//!                     partition "Heaviside impulse\nOnActions::Queue" {
//!                         :Check impulse has started\nOnActions::Triggers::ExecuteWhileLess;
//!                         :Check impulse has not ended\nOnActions::Triggers::ExecuteWhileLess;
//!                         :Apply external force\nElementary::Algebraic::Add;
//!                     }
//!                     (E)
//!                 }
//!                 partition "IO\nOnActions::Queue" {
//!                     :Check output time\nOnActions::Triggers::ExecuteUntilLess;
//!                     :Write VTK files for cells\nIO::SimpleVTKWriter;
//!                     :Write XML files\nIO::Save;
//!                     :Increment frame counter\nElementary::Algebraic::Increment;
//!                     :Advance output time\nElementary::Algebraic::Add;
//!                     (E)
//!                 }
//!                 partition "Integration pipeline\nOnActions::And" {
//!                     :Compute velocity from force balance\nElementary::Algebraic::Divide;
//!                     :Integrate position\nIntegration::ForwardEuler;
//!                     (E)
//!                 }
//!                 :Advance time\nElementary::Algebraic::Add;
//!                 :Store simulation runtime\nOnActions::StoreElapsedTime;
//!             endif
//!         endwhile( false )
//!     }
//!     (E)
//! }
//! stop
//! \enduml
//!
//! \subsection impulse_data_layout Data layout
//! The data hierarchy is set up as first thing, including the following collections and degrees of freedom:
//! - Universes - \link CompuTiX::Components::Collections::ParticleCollection ParticleCollection\endlink
//!   representing the universe which is parent of the particle collection or DoF in the data structure.
//!     - t - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Scalar> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Scalar Scalar\endlink type representing the elapsed time of the simulation.
//!     Physical dimension: \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink.
//!     - dt - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Scalar> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Scalar Scalar\endlink type representing the time-step of the simulation.
//!     Physical dimension: \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink.
//!     - t_end - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Scalar> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Scalar Scalar\endlink type representing the final time of the simulation.
//!     Physical dimension: \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink.
//!     - t_elapsed - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Scalar> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Scalar Scalar\endlink type representing the current run time.
//!     Physical dimension: \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink.
//!     - impulse_start - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Scalar> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Scalar Scalar\endlink type representing the switch-on time of the impulse, \f$t_0 - \Delta t / 2\f$.
//!     Physical dimension: \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink.
//!     - impulse_end - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Scalar> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Scalar Scalar\endlink type representing the switch-off time of the impulse, \f$t_0 + \Delta T - \Delta t / 2\f$.
//!     Physical dimension: \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink.
//!     - output_interval - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Scalar> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Scalar Scalar\endlink type representing the time interval between two outputs.
//!     Physical dimension: \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink.
//!     - next_output - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Scalar> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Scalar Scalar\endlink type representing the time of the next output.
//!     Physical dimension: \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink.
//!     - current_frame - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Count> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Count Count\endlink type representing the current output frame index.
//!     Physical dimension: \link CompuTiX::SIUnits::dimensionless \f$1\f$\endlink.
//! - Spheres - \link CompuTiX::Components::Collections::ParticleCollection ParticleCollection\endlink
//!     representing the spheres.
//!     - x - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Position> DegreeOfFreedom\endlink of
//!       \link CompuTiX::Types::Position Position\endlink type representing the spheres' centers.
//!       Physical dimension: \link CompuTiX::SIUnits::meter \f$\unit{\meter}\f$\endlink.
//!     - v - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Vector> DegreeOfFreedom\endlink of
//!       \link CompuTiX::Types::Vector Vector\endlink type representing the spheres' velocities.
//!       Physical dimension: \link CompuTiX::SIUnits::meter \f$\unit{\meter}\f$\endlink / \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink.
//!     - F - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Vector> DegreeOfFreedom\endlink of
//!       \link CompuTiX::Types::Vector Vector\endlink type representing the total force applied on the spheres, excluding the Stokes drag.
//!       Physical dimension: \link CompuTiX::SIUnits::newton \f$\unit{\newton}\f$\endlink.
//!     - F_loc - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Vector> DegreeOfFreedom\endlink of
//!       \link CompuTiX::Types::Vector Vector\endlink type representing the external impulse force.
//!       Physical dimension: \link CompuTiX::SIUnits::newton \f$\unit{\newton}\f$\endlink.
//!     - gamma - \link CompuTiX::Components::DegreesOfFreedom::DegreeOfFreedom<CompuTiX::Types::Scalar> DegreeOfFreedom\endlink of
//!     \link CompuTiX::Types::Scalar Scalar\endlink type representing the friction coefficient of the spheres with the medium.
//!     Physical dimension: \link CompuTiX::SIUnits::newton \f$\unit{\newton}\f$\endlink * \link CompuTiX::SIUnits::second \f$\unit{\second}\f$\endlink / \link CompuTiX::SIUnits::meter \f$\unit{\meter}\f$\endlink.
//!
//! \subsection impulse_parameters_values Parameters' values
//! The following table summarizes the parameters' values used and how the constants relate to each other.
//!
//! | Parameter                | Symbol               | Value      	          | Unit         	 | Derivation          	   |
//! |--------------------------|----------------------|-----------------------|------------------|-------------------------|
//! | Target time 	           | \f$t_\text{end}\f$   | \f$12\f$	          | \f$\unit{second}\f$        | \f$\text{prescribed}\f$ |
//! | Time step 	           | \f$\Delta t\f$       | \f$0.1\f$	          | \f$\unit{second}\f$        | \f$\text{prescribed}\f$ |
//! | Impulse start            | \f$t_0\f$            | \f$3\f$	          | \f$\unit{second}\f$        | \f$\text{prescribed}\f$ |
//! | Impulse duration         | \f$\Delta T\f$       | \f$3\f$	          | \f$\unit{second}\f$        | \f$\text{prescribed}\f$ |
//! | Cell's radius            | \f$r\f$		      | \f$5\f$               | \f$\unit{\micro\meter}\f$      | \f$\text{prescribed}\f$ |
//! | Initial force            | \f$F_\text{loc}\f$   | \f$\begin{pmatrix} 20 & 0 & 0 \end{pmatrix}\f$   | \f$\unit{\pico\newton}\f$   | \f$\text{free}\f$  |
//! | Friction coefficient     | \f$\gamma\f$		  | \f$7.2\f$               | \f$\unit{\kilogram\per\minute}\f$     | \f$\gamma = 0.1 F_{\text{loc}}\f$ |
//!

#include <CompuTiX/Access/Modes.h>
#include <CompuTiX/Components/Actions/ExecutableBase.h>
#include <CompuTiX/Components/Collections/PairCollection.h>
#include <CompuTiX/Components/Collections/ParticleCollection.h>
#include <CompuTiX/Components/DegreesOfFreedom/DegreeOfFreedom.h>
#include <CompuTiX/Components/Parameters/Values/ComponentList.h>
#include <CompuTiX/Components/Parameters/Values/String.h>
#include <CompuTiX/Components/Parameters/Values/path_from_root.h>
#include <CompuTiX/Components/Random/MersenneTwister.h>
#include <CompuTiX/Components/tree_to_yaml.h>
#include <CompuTiX/Particles/Particle.h>
#include <CompuTiX/Particles/ParticlesView.h>
#include <CompuTiX/Types/Public/Count.h>
#include <CompuTiX/Types/Public/Logical.h>
#include <CompuTiX/Types/Public/ParticleIndex.h>
#include <CompuTiX/Types/Public/Position.h>
#include <CompuTiX/Types/Public/Scalar.h>
#include <CompuTiX/Types/Public/Vector.h>

#include <cmath>
#include <cxxopts.hpp>
#include <stdexcept>

int main(int argc, char** argv)
{
    using namespace CompuTiX;
    using namespace Components;

    // Prepare description
    auto options = cxxopts::Options { "simulation",
        "Movement of a single cell with homogeneous friction." };

    // Add options
    {
        using std::to_string;

        auto option_adder = options.add_options();
        option_adder("h,help", "Print usage.");
        option_adder("v,verbose", "Verbose print.");
        option_adder("without-io", "Disable IO. Disables generation of VTP and save files.");
        option_adder("t,run-time", "Maximal run time [s].", cxxopts::value<Types::Scalar>()->default_value(to_string(std::numeric_limits<Types::Scalar>::max())));
        option_adder("T,sim-time", "Target simulation time [s].", cxxopts::value<Types::Scalar>()->default_value("10."));
        option_adder("dt", "Time step [s].", cxxopts::value<Types::Scalar>()->default_value("0.6"));
        option_adder("output-dir", "Output directory.", cxxopts::value<std::string>()->default_value("./"));
    }

    // Parse arguments
    const auto result = options.parse(argc, argv);

    if (result["h"].as<bool>()) {
        std::cout << options.help();

        return 0;
    }

    // ---------------------------------------
    // Generate data layout
    // ---------------------------------------
    // Create top level collection
    auto universes = Collections::ParticleCollection::create("Universes");
    if (!universes) {
        throw std::runtime_error("Failed to initialize 'Universes'.");
    }

    // Prepare cell collection
    auto spheres = universes->add(Collections::ParticleCollection::create("Spheres"));

    // Prepare DoFs for Universes
    //  - time management: current time (t), time step (dt), final time (t_end), current run time (t_elapsed), impulse start and end time (impulse_start, impulse_end)
    universes->add(DegreesOfFreedom::DegreeOfFreedom<Types::Scalar>::create("dt", SIUnits::second));
    universes->add(DegreesOfFreedom::DegreeOfFreedom<Types::Scalar>::create("t", SIUnits::second));
    universes->add(DegreesOfFreedom::DegreeOfFreedom<Types::Scalar>::create("t_end", SIUnits::second));
    universes->add(DegreesOfFreedom::DegreeOfFreedom<Types::Scalar>::create("t_elapsed", SIUnits::second));
    universes->add(DegreesOfFreedom::DegreeOfFreedom<Types::Scalar>::create("impulse_start", SIUnits::second));
    universes->add(DegreesOfFreedom::DegreeOfFreedom<Types::Scalar>::create("impulse_end", SIUnits::second));

    // - VTK writer parameters: writer interval (output_interval), time of next output (next_output), current frame index (frame)
    universes->add(DegreesOfFreedom::DegreeOfFreedom<Types::Scalar>::create("output_interval", SIUnits::second));
    universes->add(DegreesOfFreedom::DegreeOfFreedom<Types::Scalar>::create("next_output", SIUnits::second));
    universes->add(DegreesOfFreedom::DegreeOfFreedom<Types::Count>::create("current_frame", SIUnits::dimensionless));

    // Prepare DoFs for Spheres
    //  - kinematic DoFs: position (x), velocity (v)
    spheres->add(DegreesOfFreedom::DegreeOfFreedom<Types::Position>::create("x", SIUnits::meter));
    spheres->add(DegreesOfFreedom::DegreeOfFreedom<Types::Vector>::create("v", SIUnits::meter / SIUnits::second));
    // - dynamic DoFs: total force (F), external force (F_loc), friction coefficient (gamma)
    spheres->add(DegreesOfFreedom::DegreeOfFreedom<Types::Vector>::create("F", SIUnits::newton));
    spheres->add(DegreesOfFreedom::DegreeOfFreedom<Types::Vector>::create("F_loc", SIUnits::newton));
    spheres->add(DegreesOfFreedom::DegreeOfFreedom<Types::Scalar>::create("gamma", SIUnits::newton * SIUnits::second / SIUnits::meter));

    // ---------------------------------------
    // Set particles' data
    // ---------------------------------------
    // - verbosity, without_io
    const auto verbose = result["v"].as<bool>();
    const auto without_io = result["without-io"].as<bool>();

    // - Global parameters:
    // Simulation duration time
    constexpr Types::Scalar t_end = 12.; // [ s ]
    // Time-step size
    constexpr Types::Scalar dt = 0.1; // [ s ]
    // Start of impulse
    constexpr Types::Scalar t0 = 3.; // [ s ]
    // Duration of impulse
    constexpr Types::Scalar impulse_duration = 3.; // [ s ]
    // Output interval
    constexpr auto output_interval = 0.1; // [ s ]

    // - Physical and geometrical parameters:
    // Sphere radius
    constexpr Types::Scalar sphere_radius = 5e-6; // [ m ]
    // Initial external local force
    const Types::Vector F_loc = 20e-12 * Types::Vector::UnitX(); // [ N ]
    // Friction coefficient
    constexpr Types::Scalar gamma = 7.2; // [ kg / min ]

    // - IO
    const std::string output_dir = result["output-dir"].as<std::string>();

    // Create unverse and sphere
    auto universe = [&]() {
        // View for universe
        auto u_view = Particles::make_particles_view(Access::Modes::read_write, universes);
        auto u = u_view.add();

        // Set values for universe
        u.set<Types::Scalar>(Access::Modes::read_write, "dt", SIUnits::second, dt);
        u.set<Types::Scalar>(Access::Modes::read_write, "t_end", SIUnits::second, t_end);
        // Impulse switching times are shifted by half a time-step so that the impulse acts for exactly
        // impulse_duration / dt time-steps, whatever the round-off accumulated in t
        u.set<Types::Scalar>(Access::Modes::read_write, "impulse_start", SIUnits::second, t0 - dt / 2.);
        u.set<Types::Scalar>(Access::Modes::read_write, "impulse_end", SIUnits::second, t0 + impulse_duration - dt / 2.);
        u.set<Types::Scalar>(Access::Modes::read_write, "output_interval", SIUnits::second, output_interval);

        // View for spheres
        auto s_view = Particles::make_particles_view(Access::Modes::read_write, spheres);
        auto s = s_view.add(u);

        // Set values for spheres
        s.set<Types::Scalar>(Access::Modes::read_write, "gamma", SIUnits::kilogram / SIUnits::minute, gamma);
        s.set<Types::Vector>(Access::Modes::read_write, "F_loc", SIUnits::newton, F_loc);

        return u;
    }();

    // ---------------------------------------
    // Generate simulation
    // ---------------------------------------
    // Prepare simulation
    using Actions::create_executable;
    using namespace Parameters::Values;

    // create simulation itself
    auto simulation = create_executable("OnActions::And", "Simulation");
    if (!simulation) {
        throw std::runtime_error("Failed to initialize 'Simulation'.");
    }

    // add data structure
    simulation->add(universes);

    // prepare main loop
    {
        auto loop = simulation->add(create_executable("OnActions::Loop", "Loop"));

        // - condition for termination (simulation time)
        {
            auto action = loop->add(create_executable("OnActions::Triggers::ExecuteWhileLess", "Check simulation time"));
            action->set_parameter_value("a", path_from_root("Universes/t"));
            action->set_parameter_value("b", path_from_root("Universes/t_end"));
        }

        // - forces pipeline
        {
            auto forces = loop->add(create_executable("OnActions::And", "Forces pipeline"));

            // -- reset the sum of forces
            {
                auto action = forces->add(create_executable("Elementary::Reset", "Reset total force"));
                action->set_parameter_value("collection", path_from_root("Universes/Spheres"));
                action->set_parameter_value("dof", path_from_root("Universes/Spheres/F"));
            }

            // -- apply the Heaviside impulse
            {
                auto impulse = forces->add(create_executable("OnActions::Queue", "Heaviside impulse"));

                // --- check the impulse has started
                {
                    auto action = impulse->add(create_executable("OnActions::Triggers::ExecuteWhileLess", "Check impulse has started"));
                    action->set_parameter_value("a", path_from_root("Universes/impulse_start"));
                    action->set_parameter_value("b", path_from_root("Universes/t"));
                }
                // --- check the impulse has not ended
                {
                    auto action = impulse->add(create_executable("OnActions::Triggers::ExecuteWhileLess", "Check impulse has not ended"));
                    action->set_parameter_value("a", path_from_root("Universes/t"));
                    action->set_parameter_value("b", path_from_root("Universes/impulse_end"));
                }
                // --- add the external force
                {
                    auto action = impulse->add(create_executable("Elementary::Algebraic::Add", "Apply external force"));
                    action->set_parameter_value("result", path_from_root("Universes/Spheres/F"));
                    action->set_parameter_value("b", path_from_root("Universes/Spheres/F_loc"));
                }
            }
        }

        // - IO pipeline
        if (!without_io) {
            auto io_pipeline = loop->add(create_executable("OnActions::Queue", "IO"));

            // - check simulation time
            {
                auto action = io_pipeline->add(create_executable("OnActions::Triggers::ExecuteUntilLess", "Check simulation time"));
                action->set_parameter_value("a", path_from_root("Universes/t"));
                action->set_parameter_value("b", path_from_root("Universes/next_output"));
            }

            // -- write cells data
            {
                auto action = io_pipeline->add(create_executable("IO::SimpleVTKWriter", "Write VTK files for cells"));
                action->set_parameter_value("collection", path_from_root("Universes/Spheres"));
                action->set_parameter_value("file_index", path_from_root("Universes/current_frame"));
                action->set_parameter_value("filename", std::make_unique<String>(output_dir + "/Cells_{:03}.vtp"));
            }

            // -- write the whole data to XML file
            {
                auto action = io_pipeline->add(create_executable("IO::Save", "Write XML files"));
                action->set_parameter_value("root", std::make_unique<ComponentList>(path_from_root("Universes")));
                action->set_parameter_value("file_index", path_from_root("Universes/current_frame"));
                action->set_parameter_value("filename", std::make_unique<String>(output_dir + "/Universes_{:03}.xml"));
            }

            // -- increment frame counter
            {
                auto action = io_pipeline->add(create_executable("Elementary::Algebraic::Increment", "Increment frame counter"));
                action->set_parameter_value("result", path_from_root("Universes/current_frame"));
            }

            // -- advance time checkpoint
            {
                auto action = io_pipeline->add(create_executable("Elementary::Algebraic::Add", "Advance time checkpoint"));
                action->set_parameter_value("result", path_from_root("Universes/next_output"));
                action->set_parameter_value("b", path_from_root("Universes/output_interval"));
            }
        }

        // - integration pipeline
        {
            auto integration_pipeline = loop->add(create_executable("OnActions::And", "Integration pipeline"));

            // -- velocity from force balance: v = F / gamma
            {
                auto action = integration_pipeline->add(create_executable("Elementary::Algebraic::Divide", "Compute velocity from force balance"));
                action->set_parameter_value("result", path_from_root("Universes/Spheres/v"));
                action->set_parameter_value("a", path_from_root("Universes/Spheres/F"));
                action->set_parameter_value("b", path_from_root("Universes/Spheres/gamma"));
            }

            // -- position integration
            {
                auto action = integration_pipeline->add(create_executable("Integration::ForwardEuler", "Integrate position"));
                action->set_parameter_value("y", path_from_root("Universes/Spheres/x"));
                action->set_parameter_value("dy_dt", path_from_root("Universes/Spheres/v"));
                action->set_parameter_value("dt", path_from_root("Universes/dt"));
            }
        }

        // - time advance
        {
            auto action = loop->add(create_executable("Elementary::Algebraic::Add", "Advance time"));
            action->set_parameter_value("result", path_from_root("Universes/t"));
            action->set_parameter_value("b", path_from_root("Universes/dt"));
        }

        // - store elapsed time of simulation
        {
            auto action = loop->add(create_executable("OnActions::StoreElapsedTime", "Store simulation runtime"));
            action->set_parameter_value("elapsed_time", path_from_root("Universes/t_elapsed"));
            action->set_parameter_value("executable", path_from_root("Loop"));
        }
    }

    // If we are verbose print the initial tree
    if (verbose) {
        std::cout << "  Initial tree:\n"
                  << "    " << tree_to_yaml(simulation, verbose, "    ") << "\n";
    }

    // Execute simulation:
    if (!simulation->execute()) {
        throw std::runtime_error("Simulation failed.");
    }

    // Print the tree after execution
    std::cout << "- Final tree:\n"
              << "    " << tree_to_yaml(simulation, verbose, "    ") << "\n";

    auto t_elapsed = universe.get<Types::Scalar>(Access::Modes::read_only, "t_elapsed", SIUnits::second);
    auto t = universe.get<Types::Scalar>(Access::Modes::read_only, "t", SIUnits::second);
    std::cout << "  Timings:\n"
              << "    Target simulation time: " << t_end << "\n"
              << "    Final simulation time: " << t << "\n"
              << "    Elapsed time: " << t_elapsed << "\n";

    return 0;
}
