// pengiriman/utils/CatatanFormulir0284.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0284(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.list.caption'));
  lines.push(t('pengiriman.footer.help', { amount: fmtRp(total) }));
  lines.push(t ('pengiriman.form.cta'));
  return lines;
}

