// toko/pages/BantuanDialog0334.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDialog0334(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('toko.form.label'));
  lines.push(
    tp(
      "toko.count.orders",
      items.length,
    ),
  );
  lines.push(t("toko.list.caption", { amount: fmtRp(total) }));
  return lines;
}

