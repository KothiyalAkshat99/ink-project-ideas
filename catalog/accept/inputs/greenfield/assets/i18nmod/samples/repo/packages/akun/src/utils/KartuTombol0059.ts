// akun/utils/KartuTombol0059.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTombol0059(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.hint', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t("akun.detail.title", { amount: fmtRp(total) }));
  lines.push(t("akun.footer.help"));
  return lines;
}

