// akun/utils/KosongPanel0110.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPanel0110(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.header.help'));
  lines.push("pakai t('akun.form.notice') untuk teks");
  lines.push(
    tp(
      "akun.count.reviews",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.empty.caption'));
  return lines;
}

