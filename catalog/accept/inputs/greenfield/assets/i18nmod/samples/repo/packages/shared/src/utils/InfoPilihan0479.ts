// shared/utils/InfoPilihan0479.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPilihan0479(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.note', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.detail.label') untuk teks");
  lines.push(t("shared.header.hint"));
  lines.push(t('shared.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "shared.count.orders",
      items.length,
    ),
  );
  lines.push(t('shared.error.title', { amount: fmtRp(total) }));
  // TODO: t('shared.summary.note') belum ada terjemahan untuk mitra
  return lines;
}

