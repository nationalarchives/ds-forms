export const longString: (length: number) => string = (length: number) =>
  new Array(length + 1).join("A");
