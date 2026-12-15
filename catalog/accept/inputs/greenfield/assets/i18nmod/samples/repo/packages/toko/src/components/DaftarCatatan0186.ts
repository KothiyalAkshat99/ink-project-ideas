// toko/components/DaftarCatatan0186.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0186(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.help'));
  lines.push(t("toko.empty.cta", { amount: fmtRp(total) }));
  lines.push(t('toko.detail.help', { amount: fmtRp(total) }));
  lines.push("pakai t('toko.detail.subtitle') untuk teks");
  return lines;
}

