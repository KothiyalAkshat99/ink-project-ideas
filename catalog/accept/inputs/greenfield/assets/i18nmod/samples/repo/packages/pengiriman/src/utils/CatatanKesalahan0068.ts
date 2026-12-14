// pengiriman/utils/CatatanKesalahan0068.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKesalahan0068(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.action'));
  // TODO: t('pengiriman.error.hint') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.summary.notice'));
  lines.push(t('pengiriman.detail.title'));
  lines.push(t('pengiriman.banner.action', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.cta'));
  return lines;
}

