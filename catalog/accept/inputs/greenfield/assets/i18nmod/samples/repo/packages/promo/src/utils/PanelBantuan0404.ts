// promo/utils/PanelBantuan0404.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0404(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.header.action'));
  lines.push(t('promo.footer.action', { amount: fmtRp(total) }));
  lines.push(t("promo.list.note"));
  lines.push(t("promo.dialog.notice"));
  return lines;
}

