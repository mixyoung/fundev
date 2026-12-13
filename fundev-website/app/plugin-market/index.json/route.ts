import index from '../../../../docs/plugin-market/index.json';

export const dynamic = 'force-static';

export function GET() {
  return Response.json(index);
}
