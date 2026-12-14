// promo/utils/PanelKesalahan0446.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKesalahan0446(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.error.label') belum ada terjemahan untuk mitra
  lines.push(t("promo.banner.subtitle"));
  lines.push(t('promo.header.notice', { amount: fmtRp(total) }));
  lines.push(t('promo.dialog.caption'));
  // TODO: t('promo.footer.help') belum ada terjemahan untuk mitra
  lines.push(t("promo.form.label"));
  return lines;
}

