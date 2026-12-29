type Tool = { id: string; name: string; category: string; aliases?: string[] };
type Registration = { id: string; ready: boolean | null };

export const statusLabels = {
  ready: '已接入',
  issue: '需修复',
  absent: '未接入',
  unknown: '未核对',
};
export const toolTypes: Record<string, string> = {
  cli: '命令行工具',
  ide: '集成开发环境',
  assistant: '桌面助手',
};

export function combineHosts<H extends Tool, R extends Registration>(catalog: H[], project: R[] | undefined) {
  const tools = new Map(catalog.map((tool) => [tool.id, tool]));
  const registered = new Map(project?.map((row) => [row.id, row]));
  const ids = new Set([...tools.keys(), ...registered.keys()]);
  return Array.from(ids, (id) => {
    const entry = registered.get(id);
    const status: keyof typeof statusLabels = !project
      ? 'unknown'
      : !entry
        ? 'absent'
        : entry.ready === true
          ? 'ready'
          : entry.ready === false
            ? 'issue'
            : 'unknown';
    return { id, host: tools.get(id), entry, status };
  });
}

export function findHosts<R extends { id: string; host?: Tool; status: string }>(
  rows: R[],
  search: string,
  category: string,
  status: string,
) {
  const query = search.trim().toLowerCase();
  return rows.filter(
    (row) =>
      (status === 'all' || row.status === status) &&
      (category === 'all' || row.host?.category === category) &&
      [row.id, row.host?.name, ...(row.host?.aliases ?? [])].some((text) =>
        text?.toLowerCase().includes(query),
      ),
  );
}

// Keep the selected row mounted across a refresh, even if repair changes its status.
// Explicit search/filter changes and closing the details clear the selection.
export function rowsForStatus<R extends { id: string; status: string }>(
  matches: R[],
  status: string,
  expandedId: string,
) {
  const fits = (row: R) => status === 'all' || row.status === status;
  return {
    visible: matches.filter((row) => fits(row) || row.id === expandedId),
    retained: matches.some((row) => row.id === expandedId && !fits(row)),
  };
}

export function frontendChoices<T extends { id: string; platforms?: string[] }>(
  all: T[],
  platform: string,
  current: string,
  suggestedOnly: boolean,
) {
  if (!suggestedOnly || !all.some((item) => item.platforms?.includes(platform))) return all;
  return all.filter((item) => item.id === current || item.platforms?.includes(platform));
}
