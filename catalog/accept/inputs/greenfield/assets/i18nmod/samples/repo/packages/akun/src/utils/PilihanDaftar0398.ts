// akun/utils/PilihanDaftar0398.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDaftar0398(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.form.help", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.photos',
      items.length,
    ),
  );
  lines.push(t('akun.error.cta'));
  lines.push(t('akun.summary.hint'));
  lines.push(t('akun.summary.label'));
  lines.push("pakai t('akun.banner.subtitle') untuk teks");
  return lines;
}

