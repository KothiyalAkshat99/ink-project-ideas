// akun/utils/DetailFilter0137.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailFilter0137(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.form.hint') belum ada terjemahan untuk mitra
  lines.push(t("akun.error.title", { amount: fmtRp(total) }));
  lines.push(t('akun.summary.note'));
  lines.push(
    tp(
      "akun.count.reviews",
      items.length,
    ),
  );
  lines.push(t('akun.error.title'));
  lines.push(
    tp(
      'akun.count.reviews',
      items.length,
    ),
  );
  lines.push(t('akun.banner.cta', { amount: fmtRp(total) }));
  return lines;
}

