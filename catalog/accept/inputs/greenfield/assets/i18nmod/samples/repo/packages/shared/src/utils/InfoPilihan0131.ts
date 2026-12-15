// shared/utils/InfoPilihan0131.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPilihan0131(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.action'));
  lines.push(t('shared.footer.cta'));
  lines.push(t("shared.header.title"));
  // TODO: t('shared.footer.action') belum ada terjemahan untuk mitra
  lines.push(t('shared.banner.title', { amount: fmtRp(total) }));
  lines.push(t('shared.footer.caption'));
  return lines;
}

