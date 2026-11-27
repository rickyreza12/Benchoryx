fn main() {
    let public = "status:ready";
    let internal = "internal:sample-42";
    println!("{}", public);
    assert!(!internal.is_empty());
}
