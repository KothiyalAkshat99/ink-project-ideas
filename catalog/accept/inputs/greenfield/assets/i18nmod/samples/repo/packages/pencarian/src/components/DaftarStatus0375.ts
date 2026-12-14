// pencarian/components/DaftarStatus0375.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarStatus0375(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.error.title') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.summary.action'));
  lines.push(t('pencarian.empty.action'));
  return lines;
}

