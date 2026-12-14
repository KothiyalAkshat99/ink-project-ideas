// pencarian/utils/DaftarKesalahan0422.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKesalahan0422(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.caption', { amount: fmtRp(total) }));
  return lines;
}

