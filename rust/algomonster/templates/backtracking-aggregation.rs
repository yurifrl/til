//! AlgoMonster template — Backtracking - Aggregation
//! https://algo.monster/templates (choose "Backtracking - Aggregation", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn dfs(start_index: usize, additional_states: &mut T) -> i32 {
    if is_leaf(start_index) {
        return 1;
    }
    let mut ans = initial_value;
    for edge in get_edges(start_index, additional_states) {
        // if additional states:
        //     update(additional_states);
        ans = aggregate(ans, dfs(start_index + edge.len(), additional_states));
        // if additional states:
        //     revert(additional_states);
    }
    ans
}
