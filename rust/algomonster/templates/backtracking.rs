//! AlgoMonster template — Backtracking - Basic
//! https://algo.monster/templates (choose "Backtracking - Basic", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn dfs(start_index: usize, path: &mut Vec<T>, ans: &mut Vec<Vec<T>>, additional_states: &mut S) {
    if is_leaf(start_index) {
        ans.push(path.clone()); // add a copy of the path to the result
        return;
    }
    for edge in get_edges(start_index, additional_states) {
        // prune if needed
        if !is_valid(&edge) {
            continue;
        }
        path.push(edge);
        // if additional states: update(additional_states);
        dfs(start_index + edge.len(), path, ans, additional_states);
        // revert(additional_states) if necessary, e.g., permutations
        path.pop();
    }
}
