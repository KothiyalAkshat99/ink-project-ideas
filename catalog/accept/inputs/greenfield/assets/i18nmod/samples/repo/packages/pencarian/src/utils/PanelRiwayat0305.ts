// pencarian/utils/PanelRiwayat0305.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRiwayat0305(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.vouchers',
      items.length,
    ),
  );
  lines.push(t("pencarian.empty.label", { amount: fmtRp(total) }));
  return lines;
}

