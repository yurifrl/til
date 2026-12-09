//! AlgoMonster template — BFS on Graphs
//! https://algo.monster/templates (choose "BFS on Graphs", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn bfs(root: Rc<RefCell<Node>>) {
    let mut queue = VecDeque::new();
    let mut visited = HashSet::new();
    queue.push_back(Rc::clone(&root));
    visited.insert(Rc::as_ptr(&root));
    while let Some(node) = queue.pop_front() {
        for neighbor in get_neighbors(&node) {
            let ptr = Rc::as_ptr(&neighbor);
            if visited.contains(&ptr) {
                continue;
            }
            queue.push_back(Rc::clone(&neighbor));
            visited.insert(ptr);
        }
    }
}
