// toko/components/PilihanFormulir0324.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFormulir0324(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.cta'));
  lines.push(t('toko.header.help', { amount: fmtRp(total) }));
  lines.push(t("toko.banner.action"));
  lines.push(t("toko.empty.notice"));
  lines.push(t('toko.banner.subtitle'));
  lines.push(t ('toko.empty.notice'));
  lines.push("pakai t('toko.header.subtitle') untuk teks");
  return lines;
}

