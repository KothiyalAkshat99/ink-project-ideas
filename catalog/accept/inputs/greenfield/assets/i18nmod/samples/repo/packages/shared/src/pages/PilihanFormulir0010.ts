// shared/pages/PilihanFormulir0010.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFormulir0010(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.form.hint'));
  lines.push(t('shared.error.subtitle'));
  // TODO: t('shared.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push(t ('shared.form.note'));
  lines.push(t('shared.header.action'));
  return lines;
}

