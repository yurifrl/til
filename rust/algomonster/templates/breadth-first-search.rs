//! AlgoMonster template — BFS on Tree
//! https://algo.monster/templates (choose "BFS on Tree", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn bfs(root: Rc<RefCell<Node>>) -> Option<Rc<RefCell<Node>>> {
    let mut queue = VecDeque::new();
    queue.push_back(root);
    while let Some(node) = queue.pop_front() {
        for child in &node.borrow().children {
            if is_goal(child) {
                return Some(Rc::clone(child));
            }
            queue.push_back(Rc::clone(child));
        }
    }
    None
}
