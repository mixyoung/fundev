export type Point = { x: number; y: number };
export type Tool = 'rect' | 'arrow' | 'brush' | 'text';
export type Shape = { color: string } & (
  | ({ tool: 'rect'; w: number; h: number } & Point)
  | { tool: 'arrow'; x1: number; y1: number; x2: number; y2: number }
  | { tool: 'brush'; points: Point[] }
  | ({ tool: 'text'; text: string } & Point)
);
export type Trace = { tool: Exclude<Tool, 'text'>; start: Point; points: Point[]; color: string };
export function strokeFrom(trace: Trace, end: Point): Shape {
  const { start, color } = trace;
  if (trace.tool === 'rect')
    return { tool: 'rect', color, ...start, w: end.x - start.x, h: end.y - start.y };
  if (trace.tool === 'arrow')
    return { tool: 'arrow', color, x1: start.x, y1: start.y, x2: end.x, y2: end.y };
  return { tool: 'brush', color, points: [...trace.points, end] };
}

export function paintShape(context: CanvasRenderingContext2D, shape: Shape) {
  context.strokeStyle = shape.color;
  context.fillStyle = shape.color;
  context.lineWidth = 3;
  context.lineCap = 'round';
  context.lineJoin = 'round';
  if (shape.tool === 'rect') {
    context.strokeRect(shape.x, shape.y, shape.w, shape.h);
  } else if (shape.tool === 'text') {
    context.font = 'bold 16px system-ui, sans-serif';
    context.fillText(shape.text, shape.x, shape.y);
  } else if (shape.tool === 'brush') {
    context.beginPath();
    context.moveTo(shape.points[0].x, shape.points[0].y);
    for (const point of shape.points.slice(1)) context.lineTo(point.x, point.y);
    context.stroke();
  } else {
    context.beginPath();
    context.moveTo(shape.x1, shape.y1);
    context.lineTo(shape.x2, shape.y2);
    context.stroke();
    const angle = Math.atan2(shape.y2 - shape.y1, shape.x2 - shape.x1);
    const head = 12;
    context.beginPath();
    context.moveTo(shape.x2, shape.y2);
    for (const headAngle of [angle - Math.PI / 6, angle + Math.PI / 6]) {
      context.lineTo(shape.x2 - head * Math.cos(headAngle), shape.y2 - head * Math.sin(headAngle));
    }
    context.closePath();
    context.fill();
  }
}
