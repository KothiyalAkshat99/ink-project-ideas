// shared/utils/FormulirRiwayat0101.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirRiwayat0101(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'shared.count.items',
      items.length,
    ),
  );
  lines.push(t('shared.error.action'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.list.hint'));
  lines.push(t("shared.header.hint"));
  return lines;
}

