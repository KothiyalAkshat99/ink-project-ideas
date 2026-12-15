// pengiriman/components/KesalahanRingkasan0327.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRingkasan0327(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pengiriman.empty.notice'));
  lines.push(t("pengiriman.form.hint", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.caption'));
  lines.push(t('pengiriman.banner.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('pengiriman.banner.cta') untuk teks");
  lines.push("pakai t('pengiriman.dialog.cta') untuk teks");
  return lines;
}

