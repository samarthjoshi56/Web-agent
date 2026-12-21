# Execution Engine Specification

## 1. Purpose
The execution engine performs validated, policy-approved actions. It is separate from model reasoning and protocol parsing.

## 2. Core interfaces
Define typed interfaces for ActionExecutor, ExecutionContext, ActionRequest, ActionResult, PolicyDecision, and TaskStore. Exact Python types are defined during implementation.

## 3. Executor responsibilities
Each executor must accept only registered action types, validate arguments at the execution boundary, receive an explicit workspace context, enforce timeouts and output limits, return structured results, avoid hidden retries, avoid model calls, and never bypass policy approval.

## 4. Filesystem executor
Initial operations: create directory, read file, write new file, update existing file, move path, delete path.

Rules: workspace-relative paths by default; normalized and resolved path checks; symlink boundary checks; explicit overwrite behavior; approval for destructive changes; bounded file size; atomic writes where practical.

## 5. Terminal executor
Initial operation: run a process with explicit argv, working directory, environment policy, and timeout.

Rules: no implicit shell; no privilege escalation; fixed workspace context; bounded output; timeout and cancellation; capture exit code; approval according to command policy; no automatic retry for side-effecting commands.

## 6. Git executor
Initial read operations: status, diff, branch list.
Initial write operations: create branch, stage selected paths, create commit.

Rules: detect whether workspace is a Git repository; show diffs before approval for write operations; require approval for commits and working-tree changes. Remote pushes, force pushes, resets, and history rewrites are excluded from MVP.

## 7. Scheduler
The first scheduler is sequential. It validates the dependency graph, selects ready actions, waits for approval, blocks dependents after required failures, persists state, supports cancellation, and never reruns an uncertain side-effecting action automatically.

## 8. Result contract
Every executor returns action ID, type, status, timestamps, duration, bounded output or output reference, exit code when relevant, and structured error when relevant.

## 9. Observability
Record task ID, action ID, policy result, approval result, executor start and finish, process exit code, error category, and state transition. Do not record secrets or full environment dumps.
