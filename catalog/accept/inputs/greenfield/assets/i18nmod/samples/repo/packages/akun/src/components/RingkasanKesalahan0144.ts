// akun/components/RingkasanKesalahan0144.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKesalahan0144(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.label'));
  lines.push(t('akun.dialog.hint'));
  // TODO: t('akun.detail.help') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'akun.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

