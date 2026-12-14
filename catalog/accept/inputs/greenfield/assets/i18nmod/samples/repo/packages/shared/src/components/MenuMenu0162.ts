// shared/components/MenuMenu0162.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuMenu0162(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.dialog.help'));
  lines.push(t('shared.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('shared.list.cta'));
  return lines;
}

