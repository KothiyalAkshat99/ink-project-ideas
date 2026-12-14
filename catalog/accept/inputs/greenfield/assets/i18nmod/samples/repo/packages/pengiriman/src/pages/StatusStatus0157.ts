// pengiriman/pages/StatusStatus0157.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0157(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.empty.cta'));
  lines.push(t("pengiriman.list.cta"));
  // TODO: t('pengiriman.footer.note') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.footer.caption'));
  lines.push(t('pengiriman.summary.hint'));
  return lines;
}

