// pengiriman/components/DetailCatatan0252.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailCatatan0252(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.header.subtitle') untuk teks");
  lines.push(t('pengiriman.error.note', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.banner.note", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.list.help'));
  return lines;
}

