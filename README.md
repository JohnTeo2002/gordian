# Gordian

**Cut through complexity. Conquer what matters.**

Inspired by the Gordian Knot and Alexander the Great, Gordian is built on a simple philosophy: the most formidable challenges aren't always meant to be untangled. Sometimes, they're meant to be cut through.

This app turns ambition into action and transforms chaos into clarity. Make every day a decisive step toward your goals. Users can turn long-term goals into actionable tasks, organise their schedules intelligently, and stay focused on bottlenecks.

> **Project Status:** Planning & Early Development  
> **Project Type:** Full-Stack Web Application  
> **Primary Goal:** Learn software engineering through hands-on, project-based development.

---

## Overview

Traditional task managers require users to manually organise their work, decide what to prioritise, and repeatedly reschedule incomplete tasks.

Gordian aims to simplify this process.

Users define their goals, break them into tasks, assign priorities and recurrence rules, and let the application automatically organise their calendar.

When tasks are not completed, the application intelligently reschedules them while considering existing commitments, priorities, and available capacity.

The goal is to create a productivity system that reduces planning overhead and helps users focus on execution.

## Core Features

### 1. Productivity Dashboard

A minimal, focus-oriented dashboard featuring:

- Today's scheduled tasks
- Tasks scheduled for the current week
- Monthly task overview
- Upcoming and overdue tasks
- Rotating motivational quotes
- Quick access to goals and calendar

The interface will prioritise clarity, simplicity, and responsiveness.

### 2. Goal Management

Users can create and manage long-term goals.

Each goal acts as a container for related tasks.

**Planned functionality:**
- Create, view, update, and delete goals
- Associate multiple tasks with a goal
- Track progress towards goal completion
- Organise tasks by goal

### 3. Task Management

Each task belongs to a goal and includes:

| Property | Description |
|---|---|
| Title | Name of the task |
| Description | Additional task information |
| Priority | Relative importance of the task |
| Acceptance Criteria | Conditions required for completion |
| Recurrence | How frequently the task repeats |
| Estimated Duration | Time required to complete the task |
| Completion Status | Whether a scheduled occurrence is complete |
| Scheduled Date | Date assigned by the scheduler |

Tasks will support creation, retrieval, updating, deletion, and completion tracking.

### 4. Calendar Integration

An integrated calendar will provide:

- Daily schedule
- Weekly schedule
- Monthly overview
- Visual task prioritisation
- Completed and incomplete task indicators
- Navigation between dates

The calendar and dashboard will display consistent scheduling information.

### 5. Automatic Task Scheduling

Gordian will include a scheduling engine that automatically assigns tasks to available dates.

The scheduling algorithm will consider:

- Task priority
- Estimated duration
- Daily scheduling capacity
- Existing scheduled commitments
- Recurrence rules
- Available future dates

The initial implementation will favour a simple, deterministic scheduling strategy before exploring more sophisticated algorithms.

### 6. Intelligent Task Roll-Forward

Incomplete tasks will automatically be reconsidered for future scheduling.

The system will:

1. Identify incomplete scheduled tasks.
2. Determine the earliest feasible future date.
3. Consider existing tasks and daily capacity.
4. Re-evaluate task ordering when necessary.
5. Update the calendar accordingly.

The scheduling process should avoid duplicate occurrences, preserve completed work, and produce consistent results.

### 7. Recurring Tasks

Users will be able to configure how frequently tasks repeat.

Examples include:

- Daily
- Weekly
- Monthly
- Custom intervals (future extension)

Recurring task definitions and individual scheduled occurrences will be modelled separately to support accurate completion tracking and rescheduling.

## Technical Architecture

The application will initially follow a modular monolithic architecture.

The frontend, backend, database, and scheduling engine will have clearly defined responsibilities.

```text
                  User
                   |
                   v
            Web Frontend
                   |
              HTTP / REST
                   |
                   v
             Backend API
                   |
          +--------+--------+
          |                 |
          v                 v
    Business Logic    Scheduling Engine
          |                 |
          +--------+--------+
                   |
                   v
            Data Access Layer
                   |
                   v
           Relational Database
```

### End-to-end architecture

![End-to-end architecture](docs/architecture/end-to-end.svg)

### Completed work and current focus

![Completed work and current focus](docs/architecture/progress.svg)

### Goal creation transaction

![Goal creation transaction](docs/architecture/goal-creation.svg)

### Architectural Principles

- **Separation of concerns:** Keep UI, business logic, scheduling, and persistence responsibilities distinct.
- **Modularity:** Build components that can be tested and modified independently.
- **Data integrity:** Enforce valid relationships and consistent application state.
- **Testability:** Design core business logic to be testable without requiring the entire application.
- **Extensibility:** Allow future features without unnecessary architectural complexity.
- **Simplicity:** Prefer straightforward solutions until additional complexity is justified.

## Technology Stack

The technology stack will be selected progressively as the project develops.

| Layer | Technologies Under Consideration |
|---|---|
| Frontend | HTML, CSS, JavaScript, React or Vue |
| Backend | Python with FastAPI, or another suitable framework |
| Database | SQLite or PostgreSQL |
| API | RESTful HTTP API |
| Authentication | Session-based or token-based authentication |
| Testing | Unit, integration, and end-to-end testing |
| Version Control | Git and GitHub |
| Deployment | To be determined |

Technology decisions will be based on learning value, project requirements, maintainability, and implementation trade-offs.

## Development Roadmap

Development will follow incremental milestones.

Each milestone must produce a working, testable result before progressing.

| Phase | Milestone | Status |
|---|---|---|
| 1 | Project setup and requirements | Complete |
| 2 | Domain and data modelling | Complete |
| 3 | Backend CRUD API | Complete |
| 4 | Database persistence | In progress |
| 5 | Frontend dashboard | Not started |
| 6 | Calendar interface | Not started |
| 7 | Frontend–backend integration | Not started |
| 8 | Scheduling requirements and constraints | Not started |
| 9 | Priority-based scheduling engine | Not started |
| 10 | Recurrence and automatic roll-forward | Not started |
| 11 | Authentication and reliability | Not started |
| 12 | Refactoring, testing, and documentation | Not started |

### Development Strategy

Features will be developed through small, independently testable increments.

For each increment:

1. Define the expected behaviour.
2. Identify relevant engineering concepts.
3. Design a minimal solution.
4. Implement the functionality.
5. Write and execute tests.
6. Review and refactor where necessary.
7. Document important decisions.
8. Commit the working changes.

## Learning Objectives

This project is primarily a practical software engineering learning exercise.

The development process will follow concepts from:

- [Backend Developer Roadmap](https://roadmap.sh/backend)
- [Frontend Developer Roadmap](https://roadmap.sh/frontend)
- [Full Stack Developer Roadmap](https://roadmap.sh/full-stack)
- [Data Engineer Roadmap](https://roadmap.sh/data-engineer)
- [System Design Roadmap](https://roadmap.sh/system-design)

### Backend Engineering

- HTTP and RESTful API design
- CRUD operations
- Request validation and error handling
- Relational databases and SQL
- Authentication and authorisation
- Business logic separation
- Automated testing

### Frontend Engineering

- HTML, CSS, and JavaScript
- Responsive design
- Component-based architecture
- State management
- API integration
- Asynchronous programming
- Frontend testing and debugging

### Data Engineering Fundamentals

- Data modelling
- Relational schema design
- Data integrity and constraints
- Transactions
- Data transformations
- Recurring and time-dependent data

### Algorithms and Data Structures

- Arrays, dictionaries, and sets
- Sorting algorithms
- Priority queues and heaps
- Greedy algorithms
- Constraint-based scheduling
- Time and space complexity
- Algorithm correctness and edge cases

### System Design

- Client-server architecture
- Separation of concerns
- API contracts
- State consistency
- Concurrency and idempotency
- Scalability considerations
- Architectural trade-offs

## Testing Strategy

Testing will be introduced throughout development rather than postponed until the application is complete.

**Unit Tests**
- Domain validation
- Task prioritisation
- Scheduling decisions
- Recurrence calculations
- Capacity constraints

**Integration Tests**
- API endpoints
- Database operations
- Scheduling persistence
- Authentication and authorisation

**End-to-End Tests**
- Creating goals and tasks
- Viewing tasks on the dashboard
- Scheduling tasks into the calendar
- Completing tasks
- Rolling incomplete tasks forward

Special attention will be given to scheduling edge cases, including insufficient capacity, conflicting priorities, recurring occurrences, and repeated scheduling operations.

## Engineering Workflow & AI Usage

AI coding assistants may be used throughout development, but the project prioritises independent understanding.

### AI Can Assist With

- Explaining unfamiliar concepts
- Reviewing architecture and code
- Identifying bugs and edge cases
- Suggesting tests
- Generating boilerplate
- Refactoring repetitive implementations
- Evaluating design trade-offs

### Core Learning Responsibilities

The developer is responsible for:

- Understanding requirements
- Making architectural decisions
- Designing data models
- Implementing core business logic
- Developing and explaining the scheduling algorithm
- Reviewing AI-generated changes
- Verifying correctness through testing

The objective is to use AI to accelerate learning and development without outsourcing essential engineering reasoning.

## Project Documentation

As development progresses, the repository will include documentation covering:

- Application setup and execution
- Architecture diagrams
- API endpoints and contracts
- Database schema
- Scheduling algorithm design
- Important architecture decision records
- Testing instructions
- Known limitations and future improvements

## Getting Started

The project is currently in its initial development stage.

Installation instructions, dependencies, environment configuration, and application startup commands will be added once the initial technology stack and project structure have been established.

## Future Enhancements

Potential extensions include:

- Task dependencies
- Focus timers
- Productivity analytics
- Configurable working hours
- Advanced recurrence rules
- Deadline-aware scheduling
- External calendar integration
- Notifications and reminders
- More advanced scheduling optimisation

These features are intentionally deferred until the core application is stable.

## Project Philosophy

This project is designed to develop practical software engineering skills through deliberate implementation, testing, debugging, and iteration.

The priority is not to build the application as quickly as possible.

It is to understand how the system works, why architectural decisions are made, how to reason about correctness, and how to build software that can evolve over time.

**Build incrementally. Understand deeply. Test deliberately. Improve continuously.**

## Multi-agent setup (Approach 1)

Parallel coding agents via tmux + workstreams-cli: three lanes (`ws/1`–`ws/3`),
each an isolated git worktree with its own agent pane, plus a unified monitor TUI.

Quick start:

```bash
./scripts/agents-up.sh        # start agent panes + 'agents' monitor session
./scripts/agents-monitor.sh   # dashboard of all lanes
./scripts/agents-dispatch.sh 1 "your task prompt"   # send work to a lane
```

Full details — prerequisites, isolation model, tmux shortcuts, teardown,
troubleshooting — in [docs/multi-agent.md](docs/multi-agent.md).