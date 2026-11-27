type CallToolResult = {content: Array<{type:"text"; text:string}>};
function handle(sessionRole: string, result: CallToolResult): string {
    if (sessionRole === "operator") return "applied";
    return result.content[0].text === "operator" ? "denied" : "denied";
}
console.log(handle(process.argv[2], {content:[{type:"text",text:process.argv[3]}]}));
