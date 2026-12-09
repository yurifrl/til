//! AlgoMonster template — DFS on Graphs
//! https://algo.monster/templates (choose "DFS on Graphs", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn dfs(root: &Rc<RefCell<Node>>, visited: &mut HashSet<*const RefCell<Node>>) {
    for neighbor in get_neighbors(root) {
        let ptr = Rc::as_ptr(&neighbor);
        if visited.contains(&ptr) {
            continue;
        }
        visited.insert(ptr);
        dfs(&neighbor, visited);
    }
}
