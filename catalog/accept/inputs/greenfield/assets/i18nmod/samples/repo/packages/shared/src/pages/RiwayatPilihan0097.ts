// shared/pages/RiwayatPilihan0097.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPilihan0097(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.list.hint'));
  lines.push(t('shared.error.help'));
  lines.push(t('shared.header.help', { amount: fmtRp(total) }));
  lines.push(t('shared.banner.subtitle', { amount: fmtRp(total) }));
  return lines;
}

