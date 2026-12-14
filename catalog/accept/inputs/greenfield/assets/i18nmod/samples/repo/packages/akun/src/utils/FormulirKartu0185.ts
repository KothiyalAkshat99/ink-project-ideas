// akun/utils/FormulirKartu0185.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKartu0185(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.detail.label', { amount: fmtRp(total) }));
  lines.push(t('akun.summary.label'));
  lines.push(tracker.t('klik'));
  lines.push(t("akun.summary.notice", { amount: fmtRp(total) }));
  lines.push(t('akun.summary.label'));
  lines.push(t('akun.banner.caption', { amount: fmtRp(total) }));
  lines.push(t('akun.header.cta', { amount: fmtRp(total) }));
  return lines;
}

