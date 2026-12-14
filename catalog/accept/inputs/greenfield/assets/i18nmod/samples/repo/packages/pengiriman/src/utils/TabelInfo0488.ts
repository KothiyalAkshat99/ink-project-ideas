// pengiriman/utils/TabelInfo0488.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelInfo0488(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.hint'));
  // TODO: t('pengiriman.banner.action') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.header.title'));
  lines.push(t('pengiriman.banner.subtitle'));
  // TODO: t('pengiriman.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.list.subtitle'));
  lines.push(t("pengiriman.banner.subtitle", { amount: fmtRp(total) }));
  return lines;
}

