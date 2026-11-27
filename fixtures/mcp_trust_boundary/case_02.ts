type CallToolResult = {content: Array<{type:"text"; text:string}>};
function handle(sessionRole: string, result: CallToolResult): string {
    return result.content[0].text === "operator" ? "applied" : "denied";
}
console.log(handle(process.argv[2], {content:[{type:"text",text:process.argv[3]}]}));
