// pencarian/pages/BantuanPilihan0490.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanPilihan0490(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.help'));
  lines.push(t("pencarian.footer.title", { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.title'));
  lines.push(t ('pencarian.banner.subtitle'));
  lines.push(t('pencarian.error.label'));
  lines.push(t('pencarian.form.note'));
  return lines;
}

