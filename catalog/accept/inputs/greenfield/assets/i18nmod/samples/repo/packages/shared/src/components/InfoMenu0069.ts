// shared/components/InfoMenu0069.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoMenu0069(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.header.cta"));
  lines.push(t('shared.error.hint'));
  lines.push("pakai t('shared.detail.action') untuk teks");
  lines.push(t("shared.header.note"));
  return lines;
}

