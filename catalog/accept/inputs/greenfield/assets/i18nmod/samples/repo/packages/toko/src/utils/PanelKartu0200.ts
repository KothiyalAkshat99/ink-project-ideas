// toko/utils/PanelKartu0200.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKartu0200(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.header.help"));
  lines.push(t ('toko.form.hint'));
  lines.push(t('toko.empty.notice'));
  lines.push(t("toko.banner.action", { amount: fmtRp(total) }));
  lines.push(t('toko.banner.caption'));
  lines.push(t("toko.form.note"));
  return lines;
}

