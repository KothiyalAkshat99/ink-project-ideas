// akun/utils/DaftarDialog0071.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDialog0071(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.header.hint'));
  // TODO: t('akun.dialog.note') belum ada terjemahan untuk mitra
  lines.push(t('akun.list.label'));
  lines.push(
    tp(
      'akun.count.orders',
      items.length,
    ),
  );
  lines.push(t('akun.summary.help'));
  return lines;
}

