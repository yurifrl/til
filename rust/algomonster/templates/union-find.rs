//! AlgoMonster template — Union Find
//! https://algo.monster/templates (choose "Union Find", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

use std::collections::HashMap;
use std::hash::Hash;

struct UnionFind<T: Eq + Hash + Clone> {
    id: HashMap<T, T>,
}

impl<T: Eq + Hash + Clone> UnionFind<T> {
    fn new() -> Self {
        UnionFind { id: HashMap::new() }
    }

    fn find(&mut self, x: T) -> T {
        let y = self.id.get(&x).cloned().unwrap_or_else(|| x.clone());
        if y != x {
            let root = self.find(y);
            self.id.insert(x, root.clone());
            root
        } else {
            y
        }
    }

    fn union(&mut self, x: T, y: T) {
        let root_x = self.find(x);
        let root_y = self.find(y);
        self.id.insert(root_x, root_y);
    }
}
