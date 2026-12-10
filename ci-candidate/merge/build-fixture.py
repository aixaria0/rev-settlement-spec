"""Reuse pinned upstream DAG/storage helpers; append the ERTP-specific witness."""
from pathlib import Path
import sys
root=Path(sys.argv[1]); here=Path(__file__).parent
src=(root/"casper/tests/merge_determinism.rs").read_text()
# Use the production-merge fixture's imports and helpers, without modifying the
# original upstream regression file. The generated test target has one test.
head=src[:src.index("/// **Two arrival orders, one block set, one claim per block.**")]
mid=src[src.index("mod common;"):src.index("/// **The determinism property at the merge's own entry point,")]
mid=mid[:mid.index("/// Run a deploy through the runtime")]
mid=mid.replace("phlo_price: 1,","phlo_price: 0,").replace("phlo_limit: 500_000,","phlo_limit: 5_000_000,")
# No existing test body is included. Unused helper imports are harmless.
out=root/"casper/tests/ertp_merge_758.rs"
out.write_text(head+mid+(here/"witness.rs.inc").read_text())
