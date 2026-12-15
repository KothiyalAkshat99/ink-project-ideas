// shared/components/BannerFormulir0165.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerFormulir0165(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.notice'));
  lines.push(t('shared.form.hint'));
  lines.push(t("shared.summary.label", { amount: fmtRp(total) }));
  lines.push(t('shared.empty.cta', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.empty.cta'));
  return lines;
}

