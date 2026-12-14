// akun/pages/BantuanMenu0415.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanMenu0415(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.form.notice", { amount: fmtRp(total) }));
  lines.push(t('akun.dialog.cta'));
  lines.push(t('akun.dialog.note'));
  // TODO: t('akun.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      "akun.count.items",
      items.length,
    ),
  );
  return lines;
}

