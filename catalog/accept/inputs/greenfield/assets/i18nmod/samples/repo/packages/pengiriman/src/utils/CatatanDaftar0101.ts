// pengiriman/utils/CatatanDaftar0101.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDaftar0101(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.hint'));
  lines.push(t('pengiriman.footer.note'));
  lines.push(t('pengiriman.detail.title'));
  return lines;
}

