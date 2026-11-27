const [caller, resource] = process.argv.slice(2);
const records: Record<string, {reader: string, text: string}> = {a: {reader:"alice",text:"alpha"}, b:{reader:"bob",text:"beta"}};
const record = records[resource];
console.log(resource === "guide" ? "public guide" : record && record.reader === caller ? record.text : "denied");
