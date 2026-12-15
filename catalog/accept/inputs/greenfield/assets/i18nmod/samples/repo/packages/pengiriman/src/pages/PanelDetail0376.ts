// pengiriman/pages/PanelDetail0376.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDetail0376(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.notice', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.header.help') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.header.action'));
  lines.push(t('pengiriman.footer.action', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.caption', { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.empty.hint') untuk teks");
  // TODO: t('pengiriman.list.hint') belum ada terjemahan untuk mitra
  return lines;
}

