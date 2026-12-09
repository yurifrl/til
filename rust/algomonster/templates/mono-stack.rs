//! AlgoMonster template — Mono Stack
//! https://algo.monster/templates (choose "Mono Stack", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn mono_stack(insert_entries: &[i32]) {
    let mut stack: Vec<i32> = Vec::new();
    for &entry in insert_entries {
        while !stack.is_empty() && *stack.last().unwrap() <= entry {
            // Do something with the popped item here
            stack.pop();
        }
        stack.push(entry);
    }
}
