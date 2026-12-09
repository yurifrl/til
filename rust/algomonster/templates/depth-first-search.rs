//! AlgoMonster template — DFS on Tree
//! https://algo.monster/templates (choose "DFS on Tree", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn dfs(root: Option<Rc<RefCell<Node>>>, target: i32) -> Option<Rc<RefCell<Node>>> {
    let node = root?;
    if node.borrow().val == target {
        return Some(node);
    }
    if let Some(found) = dfs(node.borrow().left.clone(), target) {
        return Some(found);
    }
    dfs(node.borrow().right.clone(), target)
}
