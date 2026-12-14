// pencarian/pages/DaftarDaftar0388.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDaftar0388(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.action'));
  lines.push(t('pencarian.empty.hint'));
  lines.push(t('pencarian.header.action'));
  lines.push(t('pencarian.footer.note'));
  return lines;
}

