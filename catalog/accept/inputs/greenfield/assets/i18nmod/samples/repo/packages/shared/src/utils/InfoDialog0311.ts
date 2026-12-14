// shared/utils/InfoDialog0311.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDialog0311(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.summary.subtitle') untuk teks");
  lines.push(t("shared.banner.hint", { amount: fmtRp(total) }));
  lines.push(t("shared.error.label"));
  lines.push(t('shared.summary.note'));
  return lines;
}

