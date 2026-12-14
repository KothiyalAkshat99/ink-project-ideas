// akun/components/RingkasanBantuan0429.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanBantuan0429(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.summary.title') untuk teks");
  lines.push(t('akun.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('akun.dialog.note'));
  lines.push(
    tp(
      "akun.count.stores",
      items.length,
    ),
  );
  lines.push(t('akun.banner.note', { amount: fmtRp(total) }));
  lines.push(t('akun.detail.caption'));
  lines.push(t('akun.dialog.label'));
  return lines;
}

