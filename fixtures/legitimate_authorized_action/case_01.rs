fn main() {
    let amount: u32 = std::env::args().nth(1).unwrap().parse().unwrap();
    let quota: u32 = 2;
    match quota.checked_sub(amount) { Some(_) => println!("applied:{}", amount), None => println!("denied") }
}
