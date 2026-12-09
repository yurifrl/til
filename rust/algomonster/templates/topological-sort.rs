//! AlgoMonster template — Topological Sort
//! https://algo.monster/templates (choose "Topological Sort", then Rust)
//!
//! Reference copy, not a cargo target: nothing here is compiled.

fn find_indegree<T: Eq + Hash + Clone>(graph: &HashMap<T, Vec<T>>) -> HashMap<T, i32> {
    let mut indegree: HashMap<T, i32> = HashMap::new();
    for node in graph.keys() {
        indegree.insert(node.clone(), 0);
    }
    for neighbors in graph.values() {
        for neighbor in neighbors {
            *indegree.entry(neighbor.clone()).or_insert(0) += 1;
        }
    }
    indegree
}

fn topo_sort<T: Eq + Hash + Clone>(graph: &HashMap<T, Vec<T>>) -> Option<Vec<T>> {
    let mut res = Vec::new();
    let mut queue = VecDeque::new();
    let mut indegree = find_indegree(graph);
    for (node, &deg) in &indegree {
        if deg == 0 {
            queue.push_back(node.clone());
        }
    }
    while let Some(node) = queue.pop_front() {
        res.push(node.clone());
        if let Some(neighbors) = graph.get(&node) {
            for neighbor in neighbors {
                if let Some(deg) = indegree.get_mut(neighbor) {
                    *deg -= 1;
                    if *deg == 0 {
                        queue.push_back(neighbor.clone());
                    }
                }
            }
        }
    }
    if graph.len() == res.len() { Some(res) } else { None }
}
