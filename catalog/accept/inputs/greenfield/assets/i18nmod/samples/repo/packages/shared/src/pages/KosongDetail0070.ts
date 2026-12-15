// shared/pages/KosongDetail0070.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDetail0070(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.cta', { amount: fmtRp(total) }));
  // TODO: t('shared.error.help') belum ada terjemahan untuk mitra
  return lines;
}

