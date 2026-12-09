//! AlgoMonster template — Greedy (Sort, then One Pass)
//! https://algo.monster/templates (choose "Greedy (Sort, then One Pass)")
//!
//! Reference copy, not a cargo target: nothing here is compiled.
//
// The site has no Rust version of this template; its python version follows.

// --- python ---
// def greedy(items):
//     # 1. Sort by the greedy key (deadline, end time, size, ratio, ...)
//     items.sort(key=greedy_key)
//     result = 0
//     state = initial_state()
//     for item in items:
//         # 2. Take the item only if the locally best choice is valid
//         if is_feasible(item, state):
//             result += take(item, state)
//     # 3. Correctness relies on an exchange argument, not just passing tests
//     return result
