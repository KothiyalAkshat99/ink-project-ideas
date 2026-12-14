// ulasan/components/RiwayatCatatan0324.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatCatatan0324(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.footer.label"));
  lines.push(t("ulasan.banner.action"));
  lines.push(t('ulasan.dialog.caption'));
  lines.push(t('ulasan.detail.title'));
  return lines;
}

