// ulasan/components/PilihanKartu0003.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKartu0003(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.label'));
  lines.push(t('ulasan.header.note'));
  lines.push(t('ulasan.footer.note'));
  lines.push(t('ulasan.error.cta'));
  return lines;
}

