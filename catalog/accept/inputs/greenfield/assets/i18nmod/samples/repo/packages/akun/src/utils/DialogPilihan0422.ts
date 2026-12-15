// akun/utils/DialogPilihan0422.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogPilihan0422(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.empty.title') belum ada terjemahan untuk mitra
  // TODO: t('akun.empty.caption') belum ada terjemahan untuk mitra
  lines.push(t('akun.dialog.notice'));
  lines.push(
    tp(
      'akun.count.orders',
      items.length,
    ),
  );
  // TODO: t('akun.error.hint') belum ada terjemahan untuk mitra
  lines.push(t('akun.dialog.caption'));
  lines.push(t('akun.header.action'));
  return lines;
}

