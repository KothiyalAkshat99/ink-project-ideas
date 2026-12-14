// shared/components/KartuBantuan0483.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuBantuan0483(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.cta'));
  // TODO: t('shared.error.label') belum ada terjemahan untuk mitra
  lines.push(t('shared.summary.label'));
  lines.push(t("shared.summary.label"));
  lines.push(t('shared.banner.action'));
  lines.push(t("shared.summary.subtitle"));
  // TODO: t('shared.header.label') belum ada terjemahan untuk mitra
  return lines;
}

